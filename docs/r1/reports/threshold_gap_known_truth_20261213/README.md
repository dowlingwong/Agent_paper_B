# Threshold-gap proof and known-truth evidence

Task: `local/20261213-04`. Manuscript pin: `31a0483b0d455125d9d62ebbebf0e57942f878bd`.
No real label, evaluation, gate, C1 or sealed material was read.

## Frozen spec and implementation

- Spec commit: `6f077f7c301e9aaaf31c5671230765024b9e04c1`, SHA-256 `aa5f1d755a8a9e880ce82402f5e886f4665b3cadd0a1b8307fdf61ff8ee8c3f1`.
- `r1/c3/threshold_gap_check.py` SHA-256: `0029c8eb20c508c3978d0ca83f9af15c2ac0b36034abfb9cbd5a79b2a72ef52b`.
- `r1/tests/test_threshold_gap_check.py` SHA-256: `d1a9cf46e175ff116c3aec7fa295091fa277b14bdbe64d85f19a4a664dce19ec`.
- Focused tests: **14 passed**. Log: `tests.log`.

## Million-draw validation

```bash
TMPDIR=<fresh> COPYFILE_DISABLE=1 PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  <python> -m r1.c3.threshold_gap_check \
  --out docs/r1/reports/threshold_gap_known_truth_20261213/known_truth.json \
  --draws 1000000 --seed 20261213
```

Result: **PASS**, 10/10 Gaussian cases, the population decomposition, the evaluated all-zero-weight limit and
the degenerate exact-tie check. Output SHA-256:
`e68228b322a2eee1e707431482ffd54323c05469106e5f8bfbc4118ee9d1471b`.

Closed form and quadrature agreed within the frozen absolute and relative tolerances; no negativity or bound
violation occurred. The tiny-variance relative error is `1.15e-16` and its positive-loss tail ratio is reported
as `1.00000000000025`. The MC loss and MC-bound criteria are both reported. The identical and tiny-variance
cases had zero sampled disagreements and were reported MC-underpowered, as the spec requires. The inert case
reports 80,319 non-inert disagreements. The tail case had bound/loss ratio 1.96; the narrow-signal case 124.82,
showing substantial looseness. The zero-noise case is valid with $\tau>0$ and has zero loss at $c=t^*=0$.
The earlier result is preserved as `known_truth-superseded-49dcca693*.json`.

The discrete and Student-t stresses are explicitly labeled outside the Gaussian proposition. The discrete
stress has simulated loss 0.4992 versus Gaussian closed form 0.3450 while remaining below the Gaussian bound;
this illustrates that the closed form is not assumption-free.

## Proof and prospective spec

- Worker proof check: `docs/r1/reviews/THRESHOLD_GAP_PROOF_CHECK_20261213.md`. No algebraic discrepancy found;
  fresh independent review and the coordinator spot check remain required.
- Real-data/prospective draft: `docs/r1/proposals/THRESHOLD_GAP_REAL_DATA_SPEC_DRAFT_20261213.md`
  (`approved:false`), limited to authorized train/dev data and grouped out-of-fold fits.
