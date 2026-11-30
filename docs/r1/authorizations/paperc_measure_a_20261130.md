# Paper C measurement (a) deepthought2 retry authorization draft

Task `local/20261130-15`. R1-PAPERC-A-DT2 authorizes the resource correction
for attempt `a02`. The [first authorization](paperc_measure_a_20261127.md)
and [attempt a01 STOP record](https://github.com/dowlingwong/Agent_paper_B/blob/1746c12a61e9e03b82af3473646bcfd5290830c3/docs/r1/reports/paperc_measure_a_launch_20261130/RECORD.md)
record the original launch. The retry uses the same replay plan, seeds,
Sweep 1 harness, audit rules and summary. The key block binds the executable merge and the independently reviewed
deepthought2 runtime from Compute.

```text
task: local/20261127-19a
approved: true
paper_commit: c388646f6f5099690dfd634121c6a5acaf0e6a19
plan_sha256: 3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db
runtime_sha256: fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f
review_path: docs/r1/reviews/PAPERC_MEASURE_A_DT2_CAP_CHECK_REVIEW_20261130.md
review_sha256: fae1e6d9cc1e17eb0694a91c2a249309a033232dc9d91dec0acafc2fb7afb2d5
workers: 16
signed_by: author, 30 Nov 2026, R1-PAPERC-A-DT2 ("deepthought2 has 128 cores, can you fix this problem (or write a card to fix this overload problem and try again. We should use less than half cores")
```

Detach `$PAPER` at the reviewed executable merge in the key block.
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
The key block carries the plan SHA-256 from attempt `a01`. Compute reproduces
and verifies the exact bytes from the pinned runner and published inputs.
Assign 72 ten-seed blocks in node and numeric instance order, from 10,900,000
through 10,900,719 inclusive. Both modes of one root share its block. Each distinct
configuration at that root uses the same ten joint train/split seeds. `prepare`
checks the published registry, historical sweep, D.3 ranges and verify seeds
for collisions. The measurement (b) seed block is disjoint from these audits.
The registry recorded for `a01` had SHA-256
`15ed0260952ace21c635c4c06dadbbe3bf41c8a4a557f9cce30f8842c495f0f9`.

Report paired mean validation increments for retained edges and terminal versus
start, by node and memory mode. Stratify the first unconditional keep, summarize
subsequent recorded-minus-fresh increments and nonpositive fresh increments, and
report coverage and invalid audits. Use frozen C1 noise and regret in the same units.
The stakes floor is met if the post-first median retained increment is at least
0.5 σ_d **or** the C1 median decision regret is at least 0.1 σ_d. The OpenML nodes
are descriptive controls. R1-PAPERC-CORE follows the two measurements and the
remaining relevance checks.

Run 16 workers on deepthought2 on the 63-logical-CPU set in §3 of the
[independently reviewed Compute attestation](https://github.com/dowlingwong/Agent_paper_B/blob/13aadb0293ab46db86e3331ec54af9d0a22b62b0/docs/r1/reports/paperc_measure_a_dt2_20261130/RECORD.md).
Re-sample the set at dispatch under Paper B priority, replacing busy CPUs
as the attestation specifies. Keep a 63-CPU mask and at least ten CPUs in
reserve inside it. Compute matched the original runtime digest and timed six
plan-first jobs sequentially under the thread caps at 0.7222–33.5363 s.
Those checks used the sampled 64-CPU mask before dropping CPU 86. Both
additional jobs from the a01 diagnosis finished in under 3 s. The timing
checks did not test 16-way concurrency. The proposal budget remains 600 s. Each worker runs with `OMP_NUM_THREADS`,
`MKL_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `NUMEXPR_NUM_THREADS` set to `1`
by the runner. The runner checks all four values before it starts each
audit configuration. The original
Sweep 1 launcher set the first three caps to `1` for both memory modes. The
retry also caps NumExpr. Exact cross-host metric parity remains unverified.

Before admission, reconcile the Paper B job journal and the deepthought2
process and scheduler snapshot. Defer if Paper B needs the CPU set. Verify
the actual worker `python3` fingerprint and dependency freeze, the free CPU
reserve, the attested worker timings and free scratch and output space.
During the attempt, stop and report if Paper B needs the CPUs or if the
load attributable to this run exceeds 64.
Use fresh paths for `a02` with scratch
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
`docs/r1/authorizations/paperc_measure_a_20261130.md` and binds its SHA-256 in
R1-PAPERC-MEASURE-A-RELAUNCH, refresh published refs and use fresh paths.

```sh
taskset -c "$CPUSET" env PYTHONPATH=paperC/src \
  python -m paperc.incumbent_audits run --paper "$PAPER" \
  --published "$PUBLISHED" --plan "$PLAN" --runtime "$RUNTIME" --scratch "$SCRATCH" --out "$OUT"
```

Seal the plan, runtime attestation, per-worker journals, summary and checksums.
A missing input, failed replay, mismatched pin, invalid seed result or incomplete
audit requires STOP and preservation of the scene. Compute supplies the scratch,
output and admission recheck at dispatch. The coordinator publishes the
reviewed launch note and exact hash under R1-PAPERC-A-DT2.
