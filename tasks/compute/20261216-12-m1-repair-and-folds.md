# compute/20261216-12 — fold bundle with the right paths (first) · GLiDE inference check (tier 1)

**Accepted:** M1 rows of D3-Ultra and D3-Mini, option order. **Not accepted as model results:** Lightning and GLiDE, see `reports/20261216-m1-four-models-acceptance.md`. You reported the GLiDE pattern yourself, which was right; next time stop at the first five rows when all of them are uniform. Your STOP of the fold bundle was also correct.

**A. Fold bundle, attempt 4 approved.** The inputs are cleared train/dev rows of a tier 1 step, so reading them again is allowed. Cause of the three refusals: Local's command gave an old checkout as sweep 1 root, and no harness was set.
   - Fresh clone of research main e41a7e30f0d125fbfb6da0b438b1da73b7b80b3f (it contains the code).
   - sweep 1: paper root, index and classification from this clone. sweep 2: paper root and index from `/work/dwong/s2_audit_20261122/paper` as in Local's command (index b4697c49…; it is not on main). Tables, releases, receipts and folds as in Local's command.
   - `AR_HARNESS_ROOT` = a clean checkout of the harness commit that the A5 prompt replay used, 897d83c8efa364ec2fdd37288241cc42e01d7274; pinned tokenizers offline.
   - Before the run: import the harness and call `dataset.sweep_replay_inputs` for both sweeps alone. That finds a path problem in seconds.
   - For this step you may repair paths, environment and packages and start again in new directories without asking, as long as no pinned input, digest or line of code changes and no output directory was written. Stop for a digest or label mismatch.
   Then `kev_fold_inputs build`, counts against the L1 audit, and `-06` D: one fit end to end, report, then the other 26 within 20 GPU-h.

**B. GLiDE: is the inference sound?** Not another scoring run.
   1. Three short requests with an obvious answer from the model's own README or of that kind (for example: which of these is a colour), native BF16 on CPU, unpatched code, no split.
   2. The same three on the two cards with your patch. Compare raw logits, look for NaN or Inf per layer, and name the first layer that differs.
   3. If the CPU path answers sensibly, score the 181 rows there (estimate the time first; at most 12 h, 64 CPUs stay free). If the CPU path is uniform as well, report GLiDE as not runnable on our hardware and close it.

**C. For every model from now on:** three known-answer requests and a check that the vectors differ between rows, before any scoring.

The §4A pair (L40S 0 and 1) goes first as soon as the pilot is approved.
