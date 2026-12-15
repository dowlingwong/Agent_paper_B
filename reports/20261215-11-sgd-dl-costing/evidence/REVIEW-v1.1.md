# Independent desk review — `compute/20261215-11` design-v1.1 update

**Reviewer.** Fresh read-only subagent `sgd-dl-v11-review` (DeepSeek Harness). Did not write,
edit, delete, commit or push anything in the deliverable; script runs and arithmetic checks
were done in `/tmp`. No remote submission, lease, protected read, host job or new host probe.

**Scope.** Design-v1.1 update of the SGD-DL per-run cost, checkpoint/restoration
specification and fork-block budget, against DACBench definitions v1.1 at
`origin/main` `11c9cdf35` (`docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md`, sha256
`312625b3559fb3f7925817a26437ef09195f2a57b25c0225a597b2da4406d234`; design v1.0
`63eaf01f...` superseded), task card update on `origin/coord/coordinator`
`74a7c1de6...`, and base `origin/coord/compute` `324081cb0...`.

**Files reviewed (initial revision).**
- `reports/20261215-11-sgd-dl-costing.md` — sha256 `09b3afdde32d0652d42bbf2c450f9f9dc552b1f7004356ef2cad726600846f65`
- `evidence/compute_cost_model.py` — `12a47ee23c2cf881f052bb6cdca497a11185ba0a5374c52fdd0a56fb20c3fda4`
- `evidence/cost_model.json` — `c13283a1a07d732fbc705aef16a8a4778023516073b7af55735b6dcf72455b48`
- `evidence/cost_tables.txt` — `a34dd956dae23c942cf717fe16b6b760a3f91217be282e242098e5e9a2de939e`
- `evidence/host_facts.txt` — `c4e9ae2e8a1f9d155a59e1ad7ff0c2eab36d57c5cdf4774d4bfbfe8ef3499082` (unchanged)
- `evidence/REVIEW.md` — `bb08eedfbfeea0226aaa4352121bddd56a76122703497ea63b6f67abe4f2dbe5` (design-v1 review, preserved)

**Initial checks and verdict.** Copied the script to `/tmp`, ran
`/opt/homebrew/bin/python3 compute_cost_model.py` (Python 3.14.5): exit 0, empty stderr, all
embedded assertions passed; `cost_model.json` and `cost_tables.txt` reproduced byte-for-byte.
An independent `/tmp` checker recomputed parameters (60,362), MACs/FLOPs (5,644,288 MACs per
sample; 11,288,576 forward FLOPs per sample; 33,865,728 training FLOPs per sample;
1.52395776 TFLOPs per training epoch; 56.44288 GFLOPs per validation pass; 31.6080128 TFLOPs
per root), batch counts (352/40; last 72/8), raw byte sizes, checkpoint sizes (241,448 B
model, 241,448 B momentum, 482,896 B state, 1,448,432 B pre-fork bundle, 486,992 B minimal,
2,348,432 B all-orders bundle, 28,160 B batch-loss trace, 400,000 B optional per-example
validation losses), host timing bands and block hours, restore gate 100 epoch units = 5 root
equivalents with one root per prefix, per-prefix sizing entries and GPU-hour ranges. Verified
the v1.1 SGD-DL changes are represented: parity prefix rates (even 0.001, odd 0.01), equal
counts per split, epochs 1–5 prefix / epoch 6 branch in {0.001, 0.01, 0.05} / epochs 7–10
continuation 0.01; saved prefix fields and no “assume 0.01” restore; 18-eligible-per-prefix
floor (36 total; 40 planned at 10% attrition; 16–32-root pilot cannot fit); divergence 20-nat
ceiling, triggers, endpoint assignment (20 at failing epoch and later endpoints; branch
failing after epoch 6 keeps earlier target), failed branches scored in fitting and
evaluation, empty common-prefix root outside conditional fork estimand, infrastructure/
restoration mismatch no loss assignment; prediction Z scoring and equal-prefix reporting/
resampling. No measured timing, restore-gate, authorization, lease, training-run or remote
submission claim; no repository code/test/pinned file changed.

- **Verdict (initial): ACCEPT WITH MINORS** — no blocking defects; eight minor items listed
  (accurate planning-revision identity; remove stale design-v1 validation-frequency hedge;
  fix §2 schedule sentence; separate changed predictor/ridge rules from carried-over rules;
  size-table label fixes; explicit floor assertions; add “restores”, “under π”/same tie rule
  for constants and final deployment caveat; document attrition convention).

**Minor fixes applied and rechecked.** All eight minors were applied in the deliverable. The
reviewer performed a focused read-only recheck of the updated files:
- `reports/20261215-11-sgd-dl-costing.md` — `94b6244b4fb5ec3d2e8f0e0d0a7fd0b4564071d49a8a8c5a53f727560d97c4fd`
- `evidence/compute_cost_model.py` — `dfe88bb15638274835aadf3b7aa2953e8028cc7f10b36d95409c82d47bfcd903`
- `evidence/cost_model.json` — `53950e4d64d0661c3839c815a37efa0dc85bb1e56970c491b96e446fd5811aab`
- `evidence/cost_tables.txt` — `2a75ebe27c03b4452bfa41bb906e7970c375570d57ed31ac2747500af62ed545`
The script reran exit 0 and reproduced JSON/tables byte-for-byte; the independent checker and
stale-claim scan passed; each of the eight minors was confirmed resolved. Git status showed
only the four intended deliverable files modified against clean base `324081cb`.

**Final verdict: ACCEPTED** — all eight minors resolved; no remaining blocker or minor. The
reviewer noted the expected bindings to be completed after confirmation: create this
`REVIEW-v1.1.md`, replace the three pending evidence hashes in report §6, update the evidence
`SHA256SUMS` manifest with the changed/new evidence files, and verify `sha256sum -c SHA256SUMS`.
