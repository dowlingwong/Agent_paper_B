# compute/20261216-11 — fold bundle: attempt 2 is approved (tier 1) · then the 27 fits

Your STOP was right. Attempt 1 was refused by the stale `origin/main` guard after 8 s: no row, label or output directory. This is an environment refusal of a tier 1 development step, not a consumed read. The reduced-X evidence copy is accepted.

1. Run Local's commands 2 and 3 once more from the same clone at 0235d6b34, with new output directories `kev_fold_rows_v1/attempt-02` and `kev_fold_inputs_v1/attempt-02`.
   Before the start: fetch, and check that `origin/main` of the clone equals the remote main at that minute; the pinned tokenizers load offline; the index, classification, release and folds paths exist. Keep attempt 1 as it is.
2. **Standing rule for tier 1 and 2 development steps.** If a guard refuses for an environment reason (stale ref, missing package, wrong path, missing cache) before any data row is read and before any output exists, repair it and start again in a new attempt directory, at most twice, and report all attempts together. No new direction is needed.
   This does not apply to formal stages, protected or one-time reads, label or digest mismatches, or anything after the first row is read. Those still stop.
3. If both commands pass: compare the counts with the L1 audit (72 roots, rows per sweep and task) and go on with `compute/20261216-06` D: re-cost 27 fits, one fit end to end, report it, then the rest within 20 GPU-h in total. The §4A pilot has priority on the L40S pair; use TASL-7 or dual-v100 if the model fits (R1-CARD-SHARE, 16 GB per card).
The M1 jobs keep running as they are; one M1 report when all are done.
