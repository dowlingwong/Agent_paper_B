# Paper C measurement (b) authorization draft

Task `local/20261130-13`. Desk base `9f8edcc12a313fba89b58c31ead4b6b34982ff72`.
Scope follows R1-PAPERC-MEASURE-FIRST (b), R1-PAPERC-ROWS-CONFIRMED and the
[reviewed runbook](../../../paperC/docs/PAPERC_MEASURE_B_RUNBOOK_20261127.md).
R1-PAPERC-30NOV-DECISIONS binds the Track X proposer with thinking off.
The [bound draft spec](../proposals/PAPERC_MEASURE_B_RUN_SPEC_DRAFT_20261130.json)
has SHA-256 `695f627565159a4eae61bbd4123e78d4c2cd71ab573bf41ba3712b45bec5e39d`. The
[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/b6fe9ca3537ac54fe935d88bb507f6c3e70482fe/docs/r1/reports/paperc_joint_receipts_20261130/RECEIPT.md)
has SHA-256 `b88cb63352cbde2241593f1657fcab49a45ff8cbbf515f0a6d77a5a33615ce4e`. The key block binds the
independent joint review of the drafts and their common executable pin.

```text
task: local/20261127-19b
approved: true
paper_commit: 9f8edcc12a313fba89b58c31ead4b6b34982ff72
spec_sha256: 695f627565159a4eae61bbd4123e78d4c2cd71ab573bf41ba3712b45bec5e39d
proposer: llamacpp/gemma4_31b
review_path: docs/r1/reviews/PAPERC_MEASURE_JOINT_BINDING_REVIEW_20261130.md
review_sha256: 7acd61c221eb77c54e798963e2ac301bf92eeee82c680961f5fe974354606bd0
signed_by: author, 30 Nov 2026, in the coordinator session: "签 Paper C (a)(b)，(b) 线路 R1（Mac 两跳，本次开发运行）"
```

Use the common paper commit after its joint review. The earlier separately
reviewed runner was merged at `c3cc155d1`. Use the clean harness `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`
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
with at least ten of forty logical CPUs free and one active root. Compute
checks live Paper B dispatch, the job journal, CPU affinity and occupancy, and
the proposed Ada lease for G.5, D.3a/D.3b, P.4 and arms work before dispatch.
Reserve both resources only for a spare window. Use one shared
`/tmp/paperc_measure_b.roots.lock` on deepthought for the entire serial roster
and stage no simultaneous measurement (a) in that CPU window.

The reviewed label-free test used Ada card 2 on `ucrtasl` as `zli538`, UUID
`GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, lease
`/data1/zli538/r1_locks/gpu2.lock` and loopback port 18095. The spec binds
the GGUF, launcher and server settings. The receipt binds the exact argv and
loaded-library manifest (SHA-256
`d3f0232b356d8bfa0dafaff69e3c8e808f7d6c0ab8ec7f5b2312702961b06930`).
Two equal toy replies with an explicit seed checked determinism and
`cache_prompt=false`. Compute separately verified the D26 seed formula in
the pinned harness. The test server and its forward have stopped.

The launch row must record the accepted private loopback route and its owner.
Compute demonstrated a Mac-owned two-hop forward. Direct forwarding
originating on deepthought failed SSH authentication. The coordinator obtains
the route disposition before publishing the launch row. Any new credential
requires author approval. At dispatch and after any reconnect, Compute
rechecks the CPU window, root lock, server owner and PID, GPU UUID and lease,
server configuration and hashes, both loopback listeners and endpoint behavior.
Use `LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1` and verify thinking is off.

The 4,660-run Sweep 1 B.2 receipt suggests about four worker-slot hours for
the upper population of 2,520 fresh evaluations, before proposer latency and
staging. Use `/ceph/dwong` for output and `/ceph/srv/dwong/paperb` for seals.
The receipt recorded 331.25 TiB free on `/ceph` and 73.24 GiB free on `/tmp`.
Compute confirms space, inode availability where reported, and fresh paths
before dispatch. The spec lists the attempt identifier and per-root path
patterns. Create only the common parents before invoking the runner, which
creates each root's fresh output and scratch directories.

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
code checkout using the bound, fresh attempt paths. The serial roster lock
must be held across all root invocations.

```sh
PYTHONPATH=paperC/src python -m paperc.guarded_first_accept --paper "$PAPER" \
  --spec "$SIGNED_SPEC" --node "$NODE" --seed "$SEED" --out "$OUT" --scratch "$SCRATCH"
```

Preserve the scene and report a STOP for an invalid start, seed/runtime or
roster mismatch, a first comparison against the wrong incumbent, a kept tie,
inconsistent charging or failed audit. The coordinator presents the proposer,
budgets, seed extension and exact launch checks in one author decision, alongside
measurement (a). Review the two exact drafts together and publish their
separate launch rows after the joint signature.
