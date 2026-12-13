# Threshold-gap proof and known-truth evidence

Task: `local/20261213-04`. Manuscript pin: `31a0483b0d455125d9d62ebbebf0e57942f878bd`.
No real label, evaluation, gate, C1 or sealed material was read.

## Frozen spec and implementation

- Spec commit: `6f077f7c301e9aaaf31c5671230765024b9e04c1`, SHA-256 `aa5f1d755a8a9e880ce82402f5e886f4665b3cadd0a1b8307fdf61ff8ee8c3f1`.
- `r1/c3/threshold_gap_check.py` SHA-256: `b3cf5f0e1c4ca66a640861e043bb33ebe7d09faef8187bf612d1df5526bafa0b`.
- `r1/tests/test_threshold_gap_check.py` SHA-256: `2c8cee5f58a3193a61ad86295e6eb32c6a649117bddfd6e8c5c3f74ed882365d`.
- Focused tests: **11 passed**. Log: `tests.log`.

## Million-draw validation

```bash
TMPDIR=<fresh> COPYFILE_DISABLE=1 PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  <python> -m r1.c3.threshold_gap_check \
  --out docs/r1/reports/threshold_gap_known_truth_20261213/known_truth.json \
  --draws 1000000 --seed 20261213
```

Result: **PASS**, 10/10 Gaussian cases and the population decomposition. Output SHA-256:
`029676765d56a713d25ab62383572476ae9f7770c6dec822ad21c29c595babb0`.

Closed form and quadrature agreed within the frozen tolerances; no negativity or bound violation occurred.
The identical and tiny-variance cases had zero sampled disagreements and were reported MC-underpowered, as
the spec requires. The tail case had bound/loss ratio 1.96; the narrow-signal case 124.82, showing substantial
looseness. The zero-noise case is valid with $\tau>0$ and has zero loss at $c=t^*=0$.

The discrete and Student-t stresses are explicitly labeled outside the Gaussian proposition. The discrete
stress has simulated loss 0.4992 versus Gaussian closed form 0.3450 while remaining below the Gaussian bound;
this illustrates that the closed form is not assumption-free.

## Proof and prospective spec

- Worker proof check: `docs/r1/reviews/THRESHOLD_GAP_PROOF_CHECK_20261213.md`. No algebraic discrepancy found;
  fresh independent review and the coordinator spot check remain required.
- Real-data/prospective draft: `docs/r1/proposals/THRESHOLD_GAP_REAL_DATA_SPEC_DRAFT_20261213.md`
  (`approved:false`), limited to authorized train/dev data and grouped out-of-fold fits.
