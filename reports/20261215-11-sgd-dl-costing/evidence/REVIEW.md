# Independent desk review — compute/20261215-11 (SGD-DL costing and restoration specification)

**Reviewer.** Fresh subagent `sgd-dl-cost-review` (DeepSeek Harness, read-only review of the draft
report and evidence files; did not write the deliverable). Reviewed `reports/20261215-11-sgd-dl-costing.md`,
`compute_cost_model.py`, `cost_model.json`, `cost_tables.txt`, `host_facts.txt` and writer design v1
(`origin/writer-20261215-02-dacbench-definitions:docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md`,
sha256 `63eaf01f33c75cc4983bed77438e3fe278a0bb870103318cfd4e668e5261586e`).

**Verdict: ACCEPT WITH MINORS.** No blocking arithmetic, restoration-spec, evidence-integrity or
authorization defect. The reviewer independently recomputed parameters (60,362), MACs/FLOPs
(5,644,288 MACs/sample; 11,288,576 forward FLOPs; 33,865,728 train FLOPs/sample; 1.52395776 TFLOPs
per epoch; 31.6080128 TFLOPs per root), batches (352/40; last 72/8), raw bytes, checkpoint bundles
(482,896; 1,448,432; 2,348,432; 486,992; 28,160 B trace), host timing tables, gate cost (100 epoch
units = 5 root equivalents), sizing ceil values (8/9, 32/35, 71/79, 126/140, 197/219) and the
evidence SHA-256 manifest; re-ran the script in `/tmp` and reproduced `cost_model.json` and
`cost_tables.txt` byte-for-byte; checked design-v1 sha256 and coverage of weights/momentum, modes,
optimizer, epoch/orders, scheduler/augmentation disabled, RNG, precision flags, single-process
loader, two engineering roots, three actions twice, zero tolerance through epoch 10, sibling state
and test-loader guard; confirmed no measured timing or authorization is claimed.

**Minors raised and resolved in this revision.**
1. TASL-2 CPU fact corrected: `nproc=32`, CPU model Intel Core i9-14900KF per `canon/COMPUTE.md`,
   R1-TASL2-CPU excludes CPUs 8–11 → 28 usable logical CPUs; timing bands marked provisional and
   tables updated.
2. `host_facts.txt` now appends the actual deepthought scheduler probe (`condor_q -submitter dwong`
   0 jobs; 4 all-users running) at 22:45:06Z; mismatched 22:37Z timestamps removed/updated.
3. Units/arithmetic fixed: 3×241,448 B = 724,344 B = 0.691 MiB; block-table storage labelled MiB;
   trace-inclusive totals 192 roots ~270 MiB and 384 roots ~541 MiB.
4. Gate wording clarified: shared epochs counted once per root (2×5); uninterrupted traces fork
   from live epoch-5 state; scratch reruns per action would be 120 epoch units = 6 root equivalents.
5. Design-v1 completeness details added: seeded default initialization, unrounded per-example CE
   validation mean without RNG advance, explicit null sampler/loader RNG state with `num_workers=0`,
   code/wrapper and dataset digests in pins, predictor/ridge/tie/freeze/seed rules unchanged, and
   separate overhead accounting.
6. Review verdict wording corrected (the deliverable includes a calculation script and evidence).
7. Branch publication: the report and evidence are committed and pushed to
   `compute-20261215-11-sgd-dl-costing` and `coord/compute` with this revision.

No repository code, test or pinned file changed by this desk deliverable.
