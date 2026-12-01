# Paper C measurement (b) authorization reissue draft

Task `local/20261130-19`. Desk base `51881fbda58e17cf9b1269518cdff378a27af609`.
Attempt `20261130T1235Z-a02` follows the worker-runtime preflight STOP of
`20261130T0300Z`. That attempt stopped before the start evaluation, proposer
calls or audits. Preserve its complete STOP scene and original spec. The
[original signed note](archive/paperc_measure_b_20261127_attempt1.md) is
archived byte-for-byte from published main
`cf4ed93bd8f88d50734a1b7564c22ec45c8a9e47` (SHA-256
`71888e001b730fdee4f873f3580be021c88fd6a2130dfb4cebc9af097c62262a`).
[STOP record](../reports/paperc_b_launch_20261130/RECORD.md)
Scope follows R1-PAPERC-MEASURE-FIRST (b), R1-PAPERC-ROWS-CONFIRMED and the
[reviewed runbook](../../../paperC/docs/PAPERC_MEASURE_B_RUNBOOK_20261127.md).
R1-PAPERC-30NOV-DECISIONS binds the Track X proposer with thinking off.
The [bound reissue spec](../proposals/PAPERC_MEASURE_B_RUN_SPEC_REISSUE_20261130.json)
has SHA-256 `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f`. The
[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/b6fe9ca3537ac54fe935d88bb507f6c3e70482fe/docs/r1/reports/paperc_joint_receipts_20261130/RECEIPT.md)
has SHA-256 `b88cb63352cbde2241593f1657fcab49a45ff8cbbf515f0a6d77a5a33615ce4e`. The key block binds the
independent Tier E review of this reissue and the pinned executable.

```text
task: local/20261127-19b
approved: true
paper_commit: 9f8edcc12a313fba89b58c31ead4b6b34982ff72
spec_sha256: 355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f
proposer: llamacpp/gemma4_31b
review_path: docs/r1/reviews/PAPERC_MEASURE_B_REISSUE_REVIEW_20261130.md
review_sha256: 26faa692f65f94398adbe5b8fa19f0b56be03ce9c92d2249f7df83bc91a31c43
signed_by: author, 1 Dec 2026, in the coordinator session: "同意 Paper C (b) 按 B 重发：同一代码钉、新 attempt ID，审阅通过后即按此签名发布"
```

Use the paper commit reviewed in the original joint binding. The earlier separately
reviewed runner was merged at `c3cc155d1`. Use the clean harness `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`
(R1-PAPERC-HARNESS-PIN-SET). Use the classified Sweep 1 provenance in
[measurement (a)](PAPERC_MEASURE_A_AUTHORIZATION_DRAFT_20261130.md) as historical
context. This run starts new campaigns from the pinned harness defaults and
uses the same frozen C1 noise and regret source. It uses no Paper B audit partition.

Assign seeds 62,000–62,005 to `digits_mlp` and 62,006–62,011 to `tabular_mlp`.
The current registry, historical sweep, declared and reserved D.3 ranges and D.3
verify seeds were checked. R1-PAPERC-MEASURE-B-LAUNCH approved the worker/instance extension
`paperc_guarded_first_instances`, with half-open bounds [62,000, 62,012).
The [published registry](../../../paperC/seeds/registry_v1.json) includes it
and has SHA-256 `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733`.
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

The original launch row approved route R1 for this development run. Compute
owns the two-hop Mac forward, Mac `-L` to Ada loopback 18095 and Mac `-R` to
deepthought loopback 18095, and keeps the Mac awake during the run. At dispatch
and after any reconnect, Compute rechecks the CPU window, root lock, server
owner and PID, GPU UUID and lease, server configuration and hashes, both loopback
listeners and the endpoint digest. A lost forward is an infrastructure
re-attempt of the root under the signed route. Verify thinking is off.

The 4,660-run Sweep 1 B.2 receipt suggests about four worker-slot hours for
the upper population of 2,520 fresh evaluations, before proposer latency and
staging. Use `/ceph/dwong` for output and `/ceph/srv/dwong/paperb` for seals.
The receipt recorded 331.25 TiB free on `/ceph` and 73.24 GiB free on `/tmp`.
Compute confirms space, inode availability where reported, and fresh paths
before dispatch. The spec binds the fresh attempt identifier, per-root output and scratch
patterns, and seal destination. Confirm the new attempt destinations are
unused before creating common parents. The runner creates the root leaves.
Check both leaves are absent immediately before each root. Keep Paper B
priority and the [D.3a audit reservation](../reports/d3a_audit_window_20261130/RECORD.md#4-reserved-window-the-cb-exclusion).
Before the audit, admit roots only in the confirmed spare CPU and Ada
windows and with enough time to finish before the conservative bound in
that record. The actual chunk-49 seal triggers the reservation, which lasts
through the terminal-audit completion record.

For each root, seal the spec, start record, first comparison, ledger and events,
kept-edit replay, terminal snapshot, runtime fingerprints, counts and matched
fresh audit rows. Report trial-one acceptance, paired terminal gain, retained
increments and audit coverage per node. Using the same scale and frozen C1
regret, the stakes floor is met if median retained increment is at least 0.5 σ_d
**or** median C1 decision regret is at least 0.1 σ_d. This development readout
informs the later R1-PAPERC-CORE decision.

## Operator sequence after publication

The coordinator fills approval and signature after author approval, publishes
this note at the runner's fixed path, and appends a second
`R1-PAPERC-MEASURE-B-LAUNCH` row with the SHA-256 of those final note bytes.
The row cites the attempt-1 STOP. The original row and its archived note
remain the authority record for that attempt.

Hold the serial roster lock across all root invocations. Stage `SIGNED_SPEC`
from the published reissue spec and verify its SHA-256 against the note.
Use the clean paper and harness checkouts at the pins above. For each root,
set `NODE` and `SEED` from the spec roster and derive `OUT` and `SCRATCH`
by replacing `<node>` and `<seed>` in the spec patterns. Use the spec's
`paths.seal` for this attempt's seal. Verify the paths and both leaf
absences before invoking the runner. Set `HARNESS` to the selected pinned harness
checkout and `CPUSET` to the admitted affinity for up to 16 workers.
Refresh published authority before every root and retain the four thread
caps in the worker environment.

```sh
cd "$PAPER" || exit 1
git fetch origin || exit 1
test "$(git rev-parse HEAD)" = 9f8edcc12a313fba89b58c31ead4b6b34982ff72 || exit 1
git merge-base --is-ancestor HEAD origin/main || exit 1
test -z "$(git status --porcelain)" || exit 1
export PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH"
export AR_HARNESS_ROOT="$HARNESS"
export PYTHONPATH="$PAPER/paperC/src"
export PYTHONDONTWRITEBYTECODE=1
export LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
test "$(command -v python3)" = /ceph/dwong/r1_prepare_20261025/venv/bin/python3 || exit 1
taskset -c "$CPUSET" python3 -m paperc.guarded_first_accept --paper "$PAPER" \
  --spec "$SIGNED_SPEC" --node "$NODE" --seed "$SEED" --out "$OUT" --scratch "$SCRATCH"
```

Require the signed interpreter path, prefix, package-list hash and versions in
the preflight and retain the per-root worker runtime receipt. Preserve the
scene and report a STOP for an invalid start, seed/runtime or roster mismatch,
a first comparison against the wrong incumbent, a kept tie, inconsistent
charging or a failed audit.
