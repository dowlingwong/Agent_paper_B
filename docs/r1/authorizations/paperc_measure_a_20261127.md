# Paper C measurement (a) authorization draft

Task `local/20261130-13`. Desk base `9f8edcc12a313fba89b58c31ead4b6b34982ff72`.
Scope follows R1-PAPERC-MEASURE-FIRST (a), R1-PAPERC-ROWS-CONFIRMED and the
[reviewed runbook](../../../paperC/docs/PAPERC_MEASURE_A_RUNBOOK_20261127.md).
Joint draft under R1-PAPERC-30NOV-DECISIONS. The key block binds the independent
joint review of the drafts and their common executable pin. The [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/b6fe9ca3537ac54fe935d88bb507f6c3e70482fe/docs/r1/reports/paperc_joint_receipts_20261130/RECEIPT.md)
has SHA-256 `b88cb63352cbde2241593f1657fcab49a45ff8cbbf515f0a6d77a5a33615ce4e`.

```text
task: local/20261127-19a
approved: true
paper_commit: 9f8edcc12a313fba89b58c31ead4b6b34982ff72
plan_sha256: 3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db
runtime_sha256: fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f
review_path: docs/r1/reviews/PAPERC_MEASURE_JOINT_BINDING_REVIEW_20261130.md
review_sha256: 7acd61c221eb77c54e798963e2ac301bf92eeee82c680961f5fe974354606bd0
workers: 16
signed_by: author, 30 Nov 2026, in the coordinator session: "签 Paper C (a)(b)，(b) 线路 R1（Mac 两跳，本次开发运行）"
```

Detach `$PAPER` at the common executable commit in the key block after its
joint review. The earlier separately reviewed runner was merged at `b961fc1be`.
Stage the clean Sweep 1 harness
`6adf3859de66c4814fcf376eed59880fbd8eeaf7`. Set `$PUBLISHED` to a
separate checkout of current published `main` with a freshly fetched
`origin/main`. R1-SWEEP1-CLASSIFY preserves the authenticated collection
there. Its historical manifests record the original paper launch pin
`ccb47128aad82e331f79df4a893dbc1ee7e42f51`. Verify the original
[index](../../../results/r1/pilot/C3_sweep_index_20261028T033315Z.json) SHA-256
`812468e26c0901a6cb5b3241f44a46fd4d1d2e498d172b76d63b1e91f6d835ab` and
[classification sidecar](../../../results/r1/evidence/C3_sweep_classification_20261028.json)
SHA-256 `bb6d891c499f0fc187726ed7c8c1e1bce107a029b9106ccb95115989c0c0f1dc`.
The sidecar binds the relocated manifests and their source identities. The frozen C1
noise and regret source is `results/r1/noise/D28_REPAIR_20261027/summary.json`, SHA-256
`3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310`.
This scope uses the published Sweep 1 collection records and fresh Paper C audits.
Paper B B.2 label and evaluation partitions stay sealed for this run.

Replay all 18 roots in each of two memory modes on each of `digits_mlp`, `tabular_mlp`,
`openml_credit_approval` and `openml_ionosphere`. The plan must reproduce 144
memory-mode roots, 452 retained edges and 496 unique root/configuration jobs.
The SHA-256 in the key block is the desk reconstruction at this base. Compute
reproduces and verifies the exact bytes from the pinned runner and published inputs.
Assign 72 ten-seed blocks in node and numeric instance order, from 10,900,000
through 10,900,719 inclusive. Both modes of one root share its block. Each distinct
configuration at that root uses the same ten joint train/split seeds. The current
registry (SHA-256 `15ed0260952ace21c635c4c06dadbbe3bf41c8a4a557f9cce30f8842c495f0f9`),
historical sweep, declared and reserved D.3 ranges, verify seeds and the proposed
measurement (b) ranges were checked for intersection.

Report paired mean validation increments for retained edges and terminal versus
start, by node and memory mode. Stratify the first unconditional keep, summarize
subsequent recorded-minus-fresh increments and nonpositive fresh increments, and
report coverage and invalid audits. Use frozen C1 noise and regret in the same units.
The stakes floor is met if the post-first median retained increment is at least
0.5 σ_d **or** the C1 median decision regret is at least 0.1 σ_d. The OpenML nodes
are descriptive controls. R1-PAPERC-CORE follows the two measurements and the
remaining relevance checks.

Run on deepthought CPUs with the 16 workers in the
[published runtime and cache attestation](../reports/paperc_measure_a_runtime_20261130/RECORD.md).
Before admission, Compute reconciles its current Paper B dispatch, job journal
and deepthought process snapshot for D.3 audits and arms work. Defer if a Paper
B job needs these CPUs. Verify the actual worker `python3` fingerprint,
dependency freeze, affinity of at least 26 logical CPUs and at least ten of
forty logical CPUs free after allocating the 16 workers.
The 4,960 seed executions are the population. The earlier 4,660-run Sweep 1 B.2
receipt took 22m 44s with 16 workers. Linear scaling gives about 24 minutes and a
conservative reservation of about 6.5 worker-slot hours, before staging and any
node-mix difference. In the Compute snapshot at 02:59:31 UTC on 30 November,
`/tmp` had 73.24 GiB free and 153,654,292 free inodes against the 16 GiB scratch
estimate. `/ceph` had 331.25 TiB free and reported no inode total. Use scratch
`/tmp/paperc_measure_a_<attempt-id>`, output
`/ceph/dwong/paperc_measure_a/<attempt-id>/out` and seal
`/ceph/srv/dwong/paperb/paperc_measure_a/<attempt-id>`. Compute rechecks
available space and inodes, verifies the attempt paths are absent and confirms
the CPU window before dispatch. The runtime JSON records `free_cpu_floor: 10` and
`expected_worker` with the approved worker-runtime fingerprint.
The `caches` object has exactly `openml_credit_approval` and
`openml_ionosphere`. Each entry has the staging `path` and the
`sha256` map from every relative file path to its SHA-256.

From the pinned code checkout, reproduce `$PLAN` against published inputs.

```sh
PYTHONPATH=paperC/src python -m paperc.incumbent_audits prepare --paper "$PUBLISHED" --out "$PLAN"
```

After the coordinator publishes
`docs/r1/authorizations/paperc_measure_a_20261127.md` and binds its SHA-256 in
R1-PAPERC-MEASURE-A-LAUNCH, refresh published refs and use fresh paths.

```sh
PYTHONPATH=paperC/src python -m paperc.incumbent_audits run --paper "$PAPER" \
  --published "$PUBLISHED" --plan "$PLAN" --runtime "$RUNTIME" --scratch "$SCRATCH" --out "$OUT"
```

Seal the plan, runtime attestation, per-worker journals, summary and checksums.
A missing input, failed replay, mismatched pin, invalid seed result or incomplete
audit requires STOP and preservation of the scene. Compute supplies the scratch,
output and admission recheck at dispatch. The coordinator brings the
reviewed binding to the author together with measurement (b).
