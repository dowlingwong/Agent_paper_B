# local/20261216-06 — P0 · selector corrections (common support, known one-step outcomes, seed averaging) — DELIVERED

## Stated before the work

- **Task ID.** `local/20261216-06` (P0, after `local/20261216-02` and before `-04`/`-03` real table).
- **Pause and holder.** Owner restart active in fetched `STATE.md`; holder session
  `76a2b79d-65d0-4c04-a0d3-d6927049c233`.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`;
  `origin/coord/coordinator` `6a7551feaa0f57542302fa4901b79b66f848b31f`;
  `origin/coord/local` `956e40d79bc13877a263e439a73a09cc30a76c4e`.
- **Next action stated before the work.** Apply the three corrections to `local/20261216-03` part A on
  the existing task branch, add the three planted tests, run affected tests only, and push a follow-up
  commit on the same remote branch.

## Result (five lines)

- **Follow-up commit pushed fast-forward on the same remote task branch**
  `local-20261216-03-selectors` @
  `54403c743644575d93493aa3d69b19c47f299844` (tree
  `00afce8468c1dc6e02037da9b44202dc3e09b68a`), parent `b9672e35d11cd745ada104b8de55fcd765a244cd`.
  Files updated: `r1/c3/selector_ranking.py` sha256
  `2654d81d96db9b43f52baa757e29be0f120b94a4c2eec513f8d18b4933735ceb` and
  `r1/tests/test_selector_ranking.py` sha256
  `b2f82c521d0f0cb160d97617fa23bcffe42eccdaaf18ad8c19cc67325683a7ea`. Advertised SHA verified; no
  local branch created; no other file changed.
- **Common support fixed.** One common row set is computed per scope for all complete settings, both
  selectors and all expected seeds: audited 12-bin soft label present, known increment (audited increment
  or forced no-op known zero), and a prediction from every complete setting for every expected seed.
  Both scores and both root-bootstrap intervals use that set. Wider soft-label RPS and per-candidate
  coverage (common rows, excluded reasons, per-seed prediction rows, wider RPS rows) are separate
  fields and never enter the ranking. The row-set SHA-256 and excluded counts are reported.
- **Skip/discard fixed.** With an audited increment all three one-step outcomes are known: skip = 0
  retained / 0 charged; run+discard = 0 retained / 1 charged; run+keep = audited increment / 1 charged.
  The default no longer drops ordinary skips; missing audited increments stay out for every candidate
  and are reported as coverage, never imputed zero. Forced no-ops enter as known zero; forced duplicates
  are identical under every candidate and enter the agreement denominator only when known, otherwise
  coverage.
- **Seeds aggregated within settings.** Candidates are settings keyed by `(learning rate, step, ...)`;
  predictions are supplied per setting per seed. Per-seed scores and root values are averaged over the
  same expected seeds within each setting; a setting missing any expected seed is reported in
  `incomplete_settings` and excluded from ranking (never allowed to rank on a subset of seeds). The
  output also reports skill over any supplied training-prior/history-only baseline vectors when the
  baseline covers the common set and has nonzero mean RPS; zero/missing baseline gives `skill: null`
  with reason, no division by zero.
- **Tests / review.** Focused lane:
  `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_selector_ranking.py` →
  **9 passed, 0 failed** (0.85 s, Python 3.14.5 venv). Added planted fixtures: (a) a candidate that
  skips a harmful edit beats one that runs it; (b) a candidate missing a prediction on one row does not
  change the common-set order and wider RPS/coverage show the gap separately; (c) a set of three seeds
  averages out a lucky single seed and a missing seed is reported incomplete; plus skill baselines,
  common-set averaging, no-empty imputation, tie/tie-break, bootstrap reproducibility and fail-closed
  invalid inputs. Tier 2: Coordinator technical acceptance; no Science review/signature. Only affected
  tests were run (card instruction); the tip full suite for `local/20261216-02` was already running
  separately in the base slot and was not restarted for this correction.

## What happens next / state

- **Coordinator:** accept `-06` and carry `local-20261216-03-selectors`; `local/20261216-03` A real
  development table still waits on the card-01 counts (Compute STOP on the traindev reader ancestry
  condition; see `coord/compute` report `20261216-local01-grouped-dev-audit-stop.md`). No refit is
  authorized by `-06`; B refit estimate remains a planning estimate.
- **Local:** continue with `-04` synthetic-fixture part now (card `-06`: real-data part waits for
  `compute/20261216-05`) and `local/20261216-02` report once its tip suite completes. `-05` remains
  last/P1; D.3c P2.
- **Active jobs:** Local background job `bash-30f4908abb5b428d` runs the `local/20261216-02` tip full
  suite in the base slot; no remote job/submission/billing ID created or changed. No inherited
  temporary local name; local branches remain 20/20.
