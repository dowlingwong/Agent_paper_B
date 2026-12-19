# compute/20261219-68 addendum 4 — amended record directory

No scoring, tuning, host work or real outcome/label/increment/prediction read was performed.
Mac-local record prepared for Science scope review.

- `PROJECTION_SPEC.md` — L1-only Mac-local projection spec, keys, eligibility, lineage, budget
  conversion, join/provenance/missingness checks, host-only blockers.
- `MIXTURE_SPEC.md` — aligned 12-bin mixture, disjoint tuning/scoring source-root families,
  constant-w objective/weighting/grid/tie rule, w=1-u, §4F lineage, frozen Kev selection.
- `ANALYSIS_SPEC.md` — u conversion, phase cuts, metrics, denominators, overlapping-root
  sensitivity, paired root bootstrap, Mac CPU cap, retries, STOPs.
- `sources_manifest.json` — every source file: path, location (Mac / Git commit / host),
  SHA-256, row count/field names where allowed; blockers.
- `kev_fit_inventory.json` — all 27 Kev fits: TASL-7 source dir, deepthought verified copy,
  predictions/report SHA-256, committed status (1 committed, 26 host-only).
- `phase_prior_analysis.py`, `projection_checks.py` — stdlib analysis/check code.
- `outputs_schema.json` — JSON schema `paperb_phase_prior_analysis/v1`.
- `test_synthetic_68.py` — synthetic-only tests (70 checks; no real values).
- `synthetic_test_result.json` — test result (70 passed, 0 failed, 0.15 s CPU).
- `build_inventory.py` — source/fit inventory builder.
